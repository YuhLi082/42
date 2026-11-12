/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   coder_helper.c                                     :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: yuhli <yuhli@student.42madrid.com>         +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/06/22 01:02:04 by yuhli             #+#    #+#             */
/*   Updated: 2026/06/22 01:02:04 by yuhli            ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"

int	handle_cancel(t_sim *sim, t_coder *coder, t_req *req)
{
	req->cancelled = 1;
	coder->request = NULL;
	pthread_mutex_unlock(&sim->mutex);
	return (0);
}

void	build_request(t_coder *coder, t_req *req, int *left, int *right)
{
	t_sim	*sim;

	sim = coder->sim;
	memset(req, 0, sizeof(*req));
	req->coder = coder;
	req->seq = sim->next_seq++;
	req->deadline = coder->last_compile_start + sim->cfg.time_to_burnout;
	*left = coder->id - 1;
	*right = coder->id % sim->cfg.number_of_coders;
	coder->request = req;
	heap_push(&sim->dongle[*left].queue, req);
	heap_push(&sim->dongle[*right].queue, req);
}

void	wait_for_grant(t_sim *sim, t_req *req)
{
	struct timespec	ts;
	struct timeval	tv;

	while (!sim->stop && !req->granted)
	{
		gettimeofday(&tv, NULL);
		ts.tv_sec = tv.tv_sec;
		ts.tv_nsec = (tv.tv_usec + 1000) * 1000;
		if (ts.tv_nsec >= 1000000000L)
		{
			ts.tv_sec++;
			ts.tv_nsec -= 1000000000L;
		}
		pthread_cond_timedwait(&sim->cond, &sim->mutex, &ts);
		schedule_requests(sim);
	}
}

int	wait_single_coder(t_sim *sim)
{
	struct timespec	ts;
	struct timeval	tv;

	while (!sim->stop)
	{
		gettimeofday(&tv, NULL);
		ts.tv_sec = tv.tv_sec;
		ts.tv_nsec = (tv.tv_usec + 1000) * 1000;
		if (ts.tv_nsec >= 1000000000L)
		{
			ts.tv_sec++;
			ts.tv_nsec -= 1000000000L;
		}
		pthread_cond_timedwait(&sim->cond, &sim->mutex, &ts);
	}
	pthread_mutex_unlock(&sim->mutex);
	return (0);
}
